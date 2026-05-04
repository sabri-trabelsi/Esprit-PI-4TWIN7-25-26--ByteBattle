import { Test, TestingModule } from '@nestjs/testing';
import { JudgeService } from './judge.service';
import { SandboxService, EvaluationResult, ExecutionResult } from '../sandbox/sandbox.service';
import { PrismaService } from '../prisma/prisma.service';

const mockSandbox = {
  evaluateAgainstTests: jest.fn(),
  executeCode: jest.fn(),
};

const mockPrisma = {
  submission: {
    update: jest.fn(),
  },
};

const acEvaluation: EvaluationResult = {
  verdict: 'AC',
  passed: 3,
  total: 3,
  totalTimeMs: 120,
  maxMemMb: 14.5,
  results: [],
};

const waEvaluation: EvaluationResult = {
  verdict: 'WA',
  passed: 1,
  total: 3,
  totalTimeMs: 80,
  maxMemMb: 10.0,
  results: [],
};

const tests = [
  { input: '', expectedOutput: 'hello' },
  { input: '1', expectedOutput: '2' },
  { input: '2', expectedOutput: '4' },
];

describe('JudgeService', () => {
  let service: JudgeService;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [
        JudgeService,
        { provide: SandboxService, useValue: mockSandbox },
        { provide: PrismaService, useValue: mockPrisma },
      ],
    }).compile();

    service = module.get<JudgeService>(JudgeService);
    jest.clearAllMocks();
  });

  it('should be defined', () => {
    expect(service).toBeDefined();
  });

  // ─── executeAndEvaluate ───────────────────────────────────────────────────────

  describe('executeAndEvaluate()', () => {
    it('should evaluate code and persist results in DB', async () => {
      mockSandbox.evaluateAgainstTests.mockResolvedValue(acEvaluation);
      mockPrisma.submission.update.mockResolvedValue({});

      const result = await service.executeAndEvaluate('sub-1', 'python', 'print("hello")', tests);

      expect(mockSandbox.evaluateAgainstTests).toHaveBeenCalledWith('python', 'print("hello")', tests);
      expect(mockPrisma.submission.update).toHaveBeenCalledWith({
        where: { id: 'sub-1' },
        data: expect.objectContaining({
          verdict: 'AC',
          score: 100,
          testsPassed: 3,
          testsTotal: 3,
          timeMs: 120,
          memMb: 14.5,
        }),
      });
      expect(result.verdict).toBe('AC');
    });

    it('should set score to 100 for AC verdict', async () => {
      mockSandbox.evaluateAgainstTests.mockResolvedValue(acEvaluation);
      mockPrisma.submission.update.mockResolvedValue({});

      await service.executeAndEvaluate('sub-1', 'python', 'code', tests);

      const updateData = mockPrisma.submission.update.mock.calls[0][0].data;
      expect(updateData.score).toBe(100);
    });

    it('should compute partial score for WA verdict (1/3 → 33)', async () => {
      mockSandbox.evaluateAgainstTests.mockResolvedValue(waEvaluation);
      mockPrisma.submission.update.mockResolvedValue({});

      await service.executeAndEvaluate('sub-1', 'python', 'code', tests);

      const updateData = mockPrisma.submission.update.mock.calls[0][0].data;
      expect(updateData.score).toBe(33);
      expect(updateData.verdict).toBe('WA');
    });

    it('should compute score = 0 when passed = 0', async () => {
      const zeroEval: EvaluationResult = { ...waEvaluation, passed: 0, total: 5 };
      mockSandbox.evaluateAgainstTests.mockResolvedValue(zeroEval);
      mockPrisma.submission.update.mockResolvedValue({});

      await service.executeAndEvaluate('sub-1', 'python', 'code', tests);

      const updateData = mockPrisma.submission.update.mock.calls[0][0].data;
      expect(updateData.score).toBe(0);
    });

    it('should return the raw evaluation result', async () => {
      mockSandbox.evaluateAgainstTests.mockResolvedValue(acEvaluation);
      mockPrisma.submission.update.mockResolvedValue({});

      const result = await service.executeAndEvaluate('sub-1', 'python', 'code', tests);

      expect(result).toEqual(acEvaluation);
    });
  });

  // ─── runCode ─────────────────────────────────────────────────────────────────

  describe('runCode()', () => {
    it('should delegate to sandbox.executeCode with empty stdin', async () => {
      const execResult: ExecutionResult = {
        stdout: 'Hello World',
        stderr: '',
        timeMs: 45,
        memMb: 8.0,
        exitCode: 0,
      };
      mockSandbox.executeCode.mockResolvedValue(execResult);

      const result = await service.runCode('javascript', 'console.log("Hello World")');

      expect(mockSandbox.executeCode).toHaveBeenCalledWith(
        'javascript',
        'console.log("Hello World")',
        '',
      );
      expect(result.stdout).toBe('Hello World');
    });

    it('should return the execution result as-is from sandbox', async () => {
      const execResult: ExecutionResult = {
        stdout: '',
        stderr: 'SyntaxError',
        timeMs: 10,
        memMb: 5.0,
        exitCode: 1,
      };
      mockSandbox.executeCode.mockResolvedValue(execResult);

      const result = await service.runCode('python', 'def bad syntax:');

      expect(result).toEqual(execResult);
    });
  });

  // ─── evaluateOnly ─────────────────────────────────────────────────────────────

  describe('evaluateOnly()', () => {
    it('should call sandbox and return result WITHOUT persisting to DB', async () => {
      mockSandbox.evaluateAgainstTests.mockResolvedValue(acEvaluation);

      const result = await service.evaluateOnly('cpp', 'int main(){}', tests);

      expect(mockSandbox.evaluateAgainstTests).toHaveBeenCalledWith('cpp', 'int main(){}', tests);
      expect(result).toEqual(acEvaluation);
      expect(mockPrisma.submission.update).not.toHaveBeenCalled();
    });

    it('should return WA result without updating DB', async () => {
      mockSandbox.evaluateAgainstTests.mockResolvedValue(waEvaluation);

      const result = await service.evaluateOnly('java', 'class Main{}', tests);

      expect(result.verdict).toBe('WA');
      expect(mockPrisma.submission.update).not.toHaveBeenCalled();
    });
  });
});
